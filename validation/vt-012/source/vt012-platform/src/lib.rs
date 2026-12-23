//! VT-012: the platform library of the prototype (KOS-ARC-03, CR-4).
//!
//! Every `unsafe` block of the prototype is in this file, and each holds one
//! operation. The other crates set `unsafe_code` to `forbid`. A prototype of a
//! validation task; it never becomes a component of the product.

use std::ffi::{CStr, c_char, c_int};
use std::io;
use std::mem::{MaybeUninit, size_of};
use std::os::fd::{AsRawFd, BorrowedFd, FromRawFd, OwnedFd};
use std::os::unix::net::UnixStream;
use std::process::{Child, Command, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};

pub use libc::{LOG_ERR, LOG_INFO, LOG_WARNING};

unsafe extern "C" {
    /// auth_userokay(3) of <bsd_auth.h>; the crate libc does not declare it.
    fn auth_userokay(
        name: *mut c_char,
        style: *mut c_char,
        kind: *mut c_char,
        password: *mut c_char,
    ) -> c_int;
}

fn check(result: c_int) -> io::Result<()> {
    if result == -1 {
        Err(io::Error::last_os_error())
    } else {
        Ok(())
    }
}

/// Overwrites a buffer in a way that the compiler does not remove.
pub fn wipe(buffer: &mut [u8]) {
    // SAFETY: the pointer and the length are those of one live slice.
    unsafe { libc::explicit_bzero(buffer.as_mut_ptr().cast(), buffer.len()) }
}

/// pledge(2) for this process. The promises of executed programs stay unset.
pub fn pledge(promises: &CStr) -> io::Result<()> {
    // SAFETY: `promises` is a NUL-terminated string that outlives the call; a
    // null second argument leaves the promises of executed programs unset.
    check(unsafe { libc::pledge(promises.as_ptr(), std::ptr::null()) })
}

/// unveil(2) of one path.
pub fn unveil(path: &CStr, permissions: &CStr) -> io::Result<()> {
    // SAFETY: both are NUL-terminated strings that outlive the call.
    check(unsafe { libc::unveil(path.as_ptr(), permissions.as_ptr()) })
}

/// Ends the list of unveiled paths.
pub fn unveil_lock() -> io::Result<()> {
    // SAFETY: two null pointers are the documented form that locks the list.
    check(unsafe { libc::unveil(std::ptr::null(), std::ptr::null()) })
}

/// The user ID of the peer of a local socket, from getpeereid(3).
pub fn peer_user(stream: &UnixStream) -> io::Result<u32> {
    let mut user: libc::uid_t = 0;
    let mut group: libc::gid_t = 0;
    // SAFETY: the descriptor is open while `stream` is borrowed, and both
    // pointers refer to live values of the expected types.
    check(unsafe { libc::getpeereid(stream.as_raw_fd(), &mut user, &mut group) })?;
    Ok(user)
}

/// auth_userokay(3) with no style and no type: the list `auth` of the login
/// class of the account applies. `password` is a NUL-terminated string in a
/// buffer, which the function of the library overwrites.
pub fn check_password(name: &CStr, password: &mut [u8]) -> bool {
    if !password.contains(&0) {
        return false;
    }
    let mut name = name.to_bytes_with_nul().to_vec();
    // SAFETY: `name` and `password` are live, writable, NUL-terminated buffers;
    // the two null pointers select the default style and type.
    let accepted = unsafe {
        auth_userokay(
            name.as_mut_ptr().cast(),
            std::ptr::null_mut(),
            std::ptr::null_mut(),
            password.as_mut_ptr().cast(),
        )
    };
    wipe(password);
    accepted != 0
}

/// Changes the root directory to `directory` and the working directory to it.
pub fn enter_root(directory: &CStr) -> io::Result<()> {
    // SAFETY: `directory` is a NUL-terminated string that outlives the call.
    check(unsafe { libc::chroot(directory.as_ptr()) })?;
    std::env::set_current_dir("/")
}

/// Gives up root: one supplementary group, then group and user, all three.
pub fn drop_identity(user: u32, group: u32) -> io::Result<()> {
    let groups = [group];
    // SAFETY: the pointer refers to an array of the stated length, one.
    check(unsafe { libc::setgroups(1, groups.as_ptr()) })?;
    // SAFETY: the call takes values only.
    check(unsafe { libc::setresgid(group, group, group) })?;
    // SAFETY: the call takes values only.
    check(unsafe { libc::setresuid(user, user, user) })
}

/// daemon(3): a new session without a controlling terminal.
pub fn daemonize() -> io::Result<()> {
    // SAFETY: the process has one thread when this is called, so the fork
    // inside the function leaves no lock held by a thread that is gone.
    check(unsafe { libc::daemon(0, 0) })
}

/// Sets the limit of the size of a core file to zero.
pub fn disable_core_files() -> io::Result<()> {
    let none = libc::rlimit {
        rlim_cur: 0,
        rlim_max: 0,
    };
    // SAFETY: the pointer refers to a live value of the expected type.
    check(unsafe { libc::setrlimit(libc::RLIMIT_CORE, &none) })
}

/// Closes descriptor 2. For the parser, which writes to no standard error.
pub fn close_standard_error() {
    // SAFETY: the process holds no object that owns descriptor 2.
    unsafe {
        libc::close(2);
    }
}

/// The two descriptors that the executor gave the parser: the connection of the
/// client (0) and the channel to the executor (1). Given out once.
pub fn parser_streams() -> Option<(UnixStream, UnixStream)> {
    static TAKEN: AtomicBool = AtomicBool::new(false);
    if TAKEN.swap(true, Ordering::SeqCst) {
        return None;
    }
    // SAFETY: descriptor 0 is open, and this is its only owner: the flag above
    // gives it out once, and the parser does not use standard input.
    let client = unsafe { UnixStream::from_raw_fd(0) };
    // SAFETY: as above, for descriptor 1 and standard output.
    let channel = unsafe { UnixStream::from_raw_fd(1) };
    Some((client, channel))
}

/// Starts a process that executes `program` with the role `role`, with `input`
/// as descriptor 0 and `output` as descriptor 1 (KOS-SEC-03, section 5.1).
pub fn spawn_role(program: &str, role: &str, input: OwnedFd, output: OwnedFd) -> io::Result<Child> {
    Command::new(program)
        .arg(role)
        .env_clear()
        .stdin(Stdio::from(input))
        .stdout(Stdio::from(output))
        .stderr(Stdio::null())
        .spawn()
}

/// poll(2) for input on each descriptor. `true` for a descriptor on which a
/// read does not block. `None` waits without end.
pub fn wait_readable(descriptors: &[BorrowedFd<'_>], milliseconds: Option<i32>) -> io::Result<Vec<bool>> {
    let mut list: Vec<libc::pollfd> = descriptors
        .iter()
        .map(|d| libc::pollfd {
            fd: d.as_raw_fd(),
            events: libc::POLLIN,
            revents: 0,
        })
        .collect();
    let count = list.len() as libc::nfds_t;
    // SAFETY: the pointer refers to `count` live elements.
    let result = unsafe { libc::poll(list.as_mut_ptr(), count, milliseconds.unwrap_or(-1)) };
    if result == -1 {
        let error = io::Error::last_os_error();
        if error.kind() != io::ErrorKind::Interrupted {
            return Err(error);
        }
    }
    Ok(list
        .iter()
        .map(|p| p.revents & (libc::POLLIN | libc::POLLHUP | libc::POLLERR) != 0)
        .collect())
}

/// openlog(3) with the facility `authpriv` (KOS-SEC-03, section 5.8).
pub fn open_log(program: &'static CStr) {
    // SAFETY: the library keeps the pointer; the string is static.
    unsafe { libc::openlog(program.as_ptr(), libc::LOG_PID, libc::LOG_AUTHPRIV) }
}

/// syslog(3) of one line.
pub fn log(priority: c_int, line: &str) {
    let mut text: Vec<u8> = line.bytes().filter(|b| *b >= 0x20 && *b != 0x7f).collect();
    text.push(0);
    // SAFETY: the format takes one string, and `text` is NUL-terminated and
    // outlives the call.
    unsafe { libc::syslog(priority, c"%s".as_ptr(), text.as_ptr().cast::<c_char>()) }
}

/// An entry of the account database.
pub struct User {
    pub name: String,
    pub user: u32,
    pub group: u32,
}

const DATABASE_BUFFER: usize = 16 * 1024;

fn user_entry(
    query: impl FnOnce(*mut libc::passwd, *mut c_char, usize, *mut *mut libc::passwd) -> c_int,
) -> io::Result<Option<User>> {
    let mut entry = MaybeUninit::<libc::passwd>::uninit();
    let mut text = vec![0 as c_char; DATABASE_BUFFER];
    let mut found: *mut libc::passwd = std::ptr::null_mut();
    let status = query(entry.as_mut_ptr(), text.as_mut_ptr(), text.len(), &mut found);
    if status != 0 {
        return Err(io::Error::from_raw_os_error(status));
    }
    if found.is_null() {
        return Ok(None);
    }
    // SAFETY: a call that ends with status 0 and a non-null result has filled
    // the entry.
    let entry = unsafe { entry.assume_init_ref() };
    // SAFETY: the name of a filled entry is a NUL-terminated string in `text`,
    // which lives until the end of this function.
    let name = unsafe { CStr::from_ptr(entry.pw_name) };
    Ok(Some(User {
        name: name.to_string_lossy().into_owned(),
        user: entry.pw_uid,
        group: entry.pw_gid,
    }))
}

/// getpwnam_r(3).
pub fn user_by_name(name: &CStr) -> io::Result<Option<User>> {
    user_entry(|entry, text, length, found| {
        // SAFETY: the pointers come from `user_entry` with the stated length,
        // and `name` is NUL-terminated.
        unsafe { libc::getpwnam_r(name.as_ptr(), entry, text, length, found) }
    })
}

/// getpwuid_r(3).
pub fn user_by_number(user: u32) -> io::Result<Option<User>> {
    user_entry(|entry, text, length, found| {
        // SAFETY: the pointers come from `user_entry` with the stated length.
        unsafe { libc::getpwuid_r(user, entry, text, length, found) }
    })
}

/// getgrnam_r(3): the group ID and the names of the members.
pub fn group_by_name(name: &CStr) -> io::Result<Option<(u32, Vec<String>)>> {
    let mut entry = MaybeUninit::<libc::group>::uninit();
    let mut text = vec![0 as c_char; DATABASE_BUFFER];
    let mut found: *mut libc::group = std::ptr::null_mut();
    // SAFETY: the pointers refer to live objects, the buffer has the stated
    // length, and `name` is NUL-terminated.
    let status = unsafe {
        libc::getgrnam_r(
            name.as_ptr(),
            entry.as_mut_ptr(),
            text.as_mut_ptr(),
            text.len(),
            &mut found,
        )
    };
    if status != 0 {
        return Err(io::Error::from_raw_os_error(status));
    }
    if found.is_null() {
        return Ok(None);
    }
    // SAFETY: a call that ends with status 0 and a non-null result has filled
    // the entry.
    let entry = unsafe { entry.assume_init_ref() };
    let mut members = Vec::new();
    let mut index = 0;
    loop {
        // SAFETY: the list of members ends with a null pointer, and `index`
        // has not passed it.
        let slot = unsafe { entry.gr_mem.add(index) };
        // SAFETY: `slot` is an element of that list, in `text`.
        let member = unsafe { slot.read() };
        if member.is_null() {
            break;
        }
        // SAFETY: a non-null element is a NUL-terminated string in `text`.
        let member = unsafe { CStr::from_ptr(member) };
        members.push(member.to_string_lossy().into_owned());
        index += 1;
    }
    Ok(Some((entry.gr_gid, members)))
}

/// `HW_PHYSMEM64` of <sys/sysctl.h> of the release; the crate libc does not
/// declare it.
const HW_PHYSMEM64: c_int = 19;

/// The physical memory in octets, from the variable `hw.physmem64`.
pub fn physical_memory() -> io::Result<u64> {
    let name = [libc::CTL_HW, HW_PHYSMEM64];
    let mut value: i64 = 0;
    let mut length = size_of::<i64>();
    // SAFETY: the name has two elements, the old value has `length` octets,
    // and no new value is given.
    check(unsafe {
        libc::sysctl(
            name.as_ptr(),
            2,
            (&raw mut value).cast(),
            &mut length,
            std::ptr::null_mut(),
            0,
        )
    })?;
    Ok(u64::try_from(value).unwrap_or(0))
}

/// mlock(2), for row S-3 only.
#[cfg(feature = "trial")]
pub fn lock_memory(buffer: &[u8]) -> io::Result<()> {
    // SAFETY: the pointer and the length are those of one live slice.
    check(unsafe { libc::mlock(buffer.as_ptr().cast(), buffer.len()) })
}

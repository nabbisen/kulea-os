//! VT-012: the prototype of the Privileged Helper (KOS-SEC-03, sections 5 and
//! 6). One program file with two roles: without an argument it is the executor,
//! which root starts; with the argument `parser` it is a request parser, which
//! the executor starts. Never a component of the product.

#[cfg(feature = "trial")]
mod descriptor;
mod executor;
mod operations;
mod parser;
mod report;
#[cfg(feature = "trial")]
mod trial;

/// The argument that selects the role of the parser.
const PARSER_ROLE: &str = "parser";

fn main() {
    let mut arguments = std::env::args_os().skip(1);
    match (arguments.next(), arguments.next()) {
        (None, _) => executor::run(),
        (Some(role), None) if role == PARSER_ROLE => parser::run(),
        #[cfg(feature = "trial")]
        (Some(role), None) if role == descriptor::ROLE => descriptor::run(),
        _ => std::process::exit(64),
    }
}

//! Only with the feature `inspect` (row B-5, KOS-SEC-05 section 2.3, level 2):
//! the widget tree of the window is built on an X server without a real screen
//! (Xvfb), laid out by the toolkit, and read with the interfaces of the toolkit.
//! Nothing is drawn on a screen and no person looks at a capture. The package is
//! built without this module.
//!
//! `vt017-proto inspect [PERCENT [WIDTH [LONGER]]]` reads the window of the
//! program; `vt017-proto control` reads a window that is made to break each
//! property, so that the report shows that the means can find a break.
//! PERCENT is the text size (100 is the default; the setting of the resolution
//! of the desktop; 0 keeps the settings of the session, for the runs of the
//! rows V in the session), WIDTH the width that the window is asked for in pixels, and
//! LONGER the length of the status message in percent of the English text.

use std::cell::Cell;
use std::path::PathBuf;
use std::process::ExitCode;
use std::rc::Rc;
use std::time::Duration;

use gtk::glib;
use gtk::graphene::Rect;
use gtk::prelude::*;

use crate::ui;

const TARGET_MIN: f32 = 24.0; // AX-012, WCAG 2.2 success criterion 2.5.8
const TEXT_CONTRAST: f64 = 4.5; // AX-004
const COMPONENT_CONTRAST: f64 = 3.0; // AX-004
const DISPLAY: (f32, f32) = (1366.0, 768.0); // AX-006, AX-013

pub fn run(arguments: &[String], data_dir: PathBuf) -> ExitCode {
    let control = arguments[0] == "control";
    let number = |i: usize, default: i32| {
        arguments.get(i).and_then(|a| a.parse().ok()).unwrap_or(default)
    };
    let percent = number(1, 100);
    let width = number(2, 420);
    let longer = number(3, 100).max(100) as usize;

    gtk::init().expect("the toolkit could not be initialized");
    if percent > 0 {
        if let Some(settings) = gtk::Settings::default() {
            settings.set_gtk_xft_dpi(98304 * percent / 100);
        }
    }
    let app = gtk::Application::builder()
        .application_id("org.example.vt017inspect")
        .flags(gtk::gio::ApplicationFlags::NON_UNIQUE)
        .build();
    let done = Rc::new(Cell::new(false));
    app.connect_activate(move |app| {
        let window = if control {
            control_window(app)
        } else {
            ui::build(app, data_dir.clone(), crate::core::SAVE_MEANS)
        };
        window.set_default_size(width, -1);
        if !control {
            if let Some(status) = find_status(window.upcast_ref()) {
                let text = "Saved 1234 bytes to note-1.txt";
                let more = text.len() * longer / 100 - text.len();
                status.set_label(&format!("{text}{}", " abc".repeat(more / 4)));
            }
        }
        window.present();
        let (window, app, done) = (window.clone(), app.clone(), done.clone());
        glib::timeout_add_local_once(Duration::from_millis(1500), move || {
            println!(
                "inspect: {} text {percent} %, window asked {width} px, status {longer} %",
                if control { "control" } else { "program" }
            );
            if let Some(s) = gtk::Settings::default() {
                println!(
                    "settings that GTK reads: theme {:?}, font {:?}, xft-dpi {}, animations {}; GTK_THEME {:?}",
                    s.gtk_theme_name(),
                    s.gtk_font_name(),
                    s.gtk_xft_dpi(),
                    s.is_gtk_enable_animations(),
                    std::env::var("GTK_THEME").ok()
                );
            }
            report(window.upcast_ref());
            done.set(true);
            app.quit();
        });
    });
    app.run_with_args::<String>(&[]);
    ExitCode::SUCCESS
}

/// A window that breaks each property: a label cut off by an ellipsis, a
/// button of 10 by 10 pixels, two controls on the same place, and a control
/// outside the window; the text of one label is light grey on white.
fn control_window(app: &gtk::Application) -> gtk::ApplicationWindow {
    let fixed = gtk::Fixed::new();
    let cut = gtk::Label::builder()
        .label("A long message that does not fit")
        .ellipsize(gtk::pango::EllipsizeMode::End)
        .width_chars(8)
        .max_width_chars(8)
        .build();
    fixed.put(&cut, 10.0, 10.0);
    let tiny = gtk::Button::new();
    tiny.add_css_class("tiny");
    tiny.set_size_request(10, 10);
    fixed.put(&tiny, 10.0, 60.0);
    let one = gtk::Button::with_label("First");
    let two = gtk::Button::with_label("Second");
    fixed.put(&one, 100.0, 100.0);
    fixed.put(&two, 120.0, 105.0);
    let outside = gtk::Button::with_label("Outside");
    fixed.put(&outside, 600.0, 10.0);
    let pale = gtk::Label::new(Some("Pale text"));
    let css = gtk::CssProvider::new();
    css.load_from_string(
        "label.pale { color: #bbbbbb; background-color: #ffffff; }\n\
         button.tiny { min-width: 10px; min-height: 10px; padding: 0; }",
    );
    gtk::style_context_add_provider_for_display(
        &gtk::gdk::Display::default().expect("no display"),
        &css,
        gtk::STYLE_PROVIDER_PRIORITY_APPLICATION,
    );
    pale.add_css_class("pale");
    fixed.put(&pale, 10.0, 160.0);
    // The scrolled window does not ask for the size of its content, so that
    // the control "Outside" lies beyond the window.
    let scrolled = gtk::ScrolledWindow::builder()
        .hscrollbar_policy(gtk::PolicyType::External)
        .vscrollbar_policy(gtk::PolicyType::External)
        .child(&fixed)
        .build();
    gtk::ApplicationWindow::builder()
        .application(app)
        .title("control")
        .default_width(300)
        .default_height(220)
        .child(&scrolled)
        .build()
}

fn find_status(root: &gtk::Widget) -> Option<gtk::Label> {
    let mut found = None;
    walk(root, &mut |w| {
        if let Some(l) = w.downcast_ref::<gtk::Label>() {
            if l.accessible_role() == gtk::AccessibleRole::Status {
                found = Some(l.clone());
            }
        }
    });
    found
}

fn walk(widget: &gtk::Widget, visit: &mut dyn FnMut(&gtk::Widget)) {
    visit(widget);
    let mut child = widget.first_child();
    while let Some(c) = child {
        walk(&c, visit);
        child = c.next_sibling();
    }
}

struct Item {
    widget: gtk::Widget,
    rect: Rect,
    target: bool,
    label: bool,
}

fn report(window: &gtk::Widget) {
    let mut items = Vec::new();
    walk(window, &mut |w| {
        if !w.is_mapped() {
            return;
        }
        let Some(rect) = w.compute_bounds(window) else { return };
        let role = w.accessible_role();
        let target = w.is_focusable() && w.is_sensitive() && w.is::<gtk::Widget>()
            && (w.is::<gtk::Button>() || w.is::<gtk::CheckButton>() || w.is::<gtk::Text>()
                || w.is::<gtk::ToggleButton>());
        let label = w.is::<gtk::Label>() || w.is::<gtk::Text>();
        println!(
            "widget {:<3} {:<22} css {:<10} role {:<10} at {:>5.0} {:>5.0} size {:>4.0} x {:>4.0} focusable {} {}",
            depth(w, window),
            w.type_().name(),
            w.css_name(),
            format!("{role:?}"),
            rect.x(),
            rect.y(),
            rect.width(),
            rect.height(),
            w.is_focusable(),
            describe(w),
        );
        items.push(Item { widget: w.clone(), rect, target, label });
    });

    // 1. Name and role.
    println!("--- name and role");
    for item in items.iter().filter(|i| i.target) {
        let w = &item.widget;
        let name = if let Some(b) = w.downcast_ref::<gtk::Button>() {
            b.label().map(|s| s.to_string())
        } else if let Some(c) = w.downcast_ref::<gtk::CheckButton>() {
            c.label().map(|s| s.to_string())
        } else {
            None
        };
        println!(
            "control {:<14} role {:?} name readable through the toolkit: {}",
            w.type_().name(),
            w.accessible_role(),
            name.map_or("no".to_string(), |n| format!("yes, \"{n}\""))
        );
    }
    // 2. Text that is cut off.
    println!("--- text cut off");
    let mut cut = 0;
    for item in items.iter().filter(|i| i.label) {
        let w = &item.widget;
        let layout = if let Some(l) = w.downcast_ref::<gtk::Label>() {
            Some(l.layout())
        } else {
            w.downcast_ref::<gtk::Text>().map(|t| w.create_pango_layout(Some(&t.text())))
        };
        let Some(layout) = layout else { continue };
        let (lw, lh) = layout.pixel_size();
        let ellipsized = layout.is_ellipsized();
        let too_wide = lw as f32 > item.rect.width() + 0.5 && !layout.is_wrapped();
        let too_high = lh as f32 > item.rect.height() + 0.5;
        if ellipsized || too_wide || too_high {
            cut += 1;
        }
        println!(
            "text {:<8} layout {lw} x {lh} in {:.0} x {:.0}: ellipsized {ellipsized}, wider {too_wide}, higher {too_high}",
            w.type_().name(),
            item.rect.width(),
            item.rect.height()
        );
    }
    println!("RESULT text cut off: {cut}");
    // 3. Overlap.
    println!("--- overlap");
    let mut overlaps = 0;
    let visible: Vec<&Item> = items.iter().filter(|i| i.target || i.label).collect();
    for (n, a) in visible.iter().enumerate() {
        for b in &visible[n + 1..] {
            if a.widget.is_ancestor(&b.widget) || b.widget.is_ancestor(&a.widget) {
                continue;
            }
            if let Some(common) = a.rect.intersection(&b.rect) {
                if common.width() > 0.5 && common.height() > 0.5 {
                    overlaps += 1;
                    println!(
                        "overlap {} and {}: {:.0} x {:.0}",
                        a.widget.type_().name(),
                        b.widget.type_().name(),
                        common.width(),
                        common.height()
                    );
                }
            }
        }
    }
    println!("RESULT overlapping controls and texts: {overlaps}");
    // 4. Inside the window and the display.
    let wr = Rect::new(0.0, 0.0, window.width() as f32, window.height() as f32);
    let outside = items
        .iter()
        .filter(|i| i.target || i.label)
        .filter(|i| {
            i.rect.x() < -0.5
                || i.rect.y() < -0.5
                || i.rect.x() + i.rect.width() > wr.width() + 0.5
                || i.rect.y() + i.rect.height() > wr.height() + 0.5
        })
        .count();
    println!(
        "window {} x {}; display {} x {}; window fits the display: {}",
        wr.width(),
        wr.height(),
        DISPLAY.0,
        DISPLAY.1,
        wr.width() <= DISPLAY.0 && wr.height() <= DISPLAY.1
    );
    println!("RESULT controls and texts outside the window: {outside}");
    // 5. Size of a target.
    println!("--- size of a target");
    let mut small = 0;
    for item in items.iter().filter(|i| i.target) {
        let low = item.rect.width() < TARGET_MIN || item.rect.height() < TARGET_MIN;
        if low {
            small += 1;
        }
        println!(
            "target {:<14} {:.0} x {:.0}{}",
            item.widget.type_().name(),
            item.rect.width(),
            item.rect.height(),
            if low { "  BELOW 24 x 24" } else { "" }
        );
    }
    println!("RESULT targets below 24 x 24: {small}");
    // 6. Contrast, from the render nodes of the widgets.
    println!("--- contrast");
    let window_background = nodes(window).background.first().copied();
    let mut low = 0;
    let mut unread = 0;
    for item in items.iter().filter(|i| i.label || i.target) {
        let seen = nodes(&item.widget);
        let limit = if item.label { TEXT_CONTRAST } else { COMPONENT_CONTRAST };
        let mut lines = Vec::new();
        let text = seen.text.first().copied();
        let own: Vec<Rgb> = seen.background.clone();
        let (bg, source) = if !own.is_empty() {
            (own, "color or gradient nodes of the widget")
        } else if let Some(w) = window_background {
            (vec![w], "color node of the window")
        } else {
            (vec![], "none")
        };
        match (item.label, text) {
            (true, Some(t)) if !bg.is_empty() => {
                let worst = bg.iter().map(|b| contrast(t, *b)).fold(f64::MAX, f64::min);
                if worst < limit {
                    low += 1;
                }
                lines.push(format!("text {:.2} to 1 against {source} (limit {limit})", worst));
            }
            _ if item.label => {
                unread += 1;
                lines.push(format!("text color or background not read ({} text nodes, {} background nodes)", seen.text.len(), seen.background.len()));
            }
            _ => {
                // A component: the better of its fill and its border against the
                // color of the window.
                let against = |colors: &[Rgb], w: Rgb| {
                    colors.iter().map(|c| contrast(*c, w)).fold(0.0, f64::max)
                };
                match (seen.background.is_empty() && seen.border.is_empty(), window_background) {
                    (false, Some(w)) => {
                        let fill = against(&seen.background, w);
                        let border = against(&seen.border, w);
                        let ratio = fill.max(border);
                        if ratio < limit {
                            low += 1;
                        }
                        lines.push(format!("component: fill {fill:.2} to 1, border {border:.2} to 1 against the window (limit {limit})"));
                    }
                    _ => {
                        unread += 1;
                        lines.push(format!("component color not read ({} background nodes)", seen.background.len()));
                    }
                }
            }
        }
        println!("contrast {:<14} {}", item.widget.type_().name(), lines.join("; "));
    }
    println!("RESULT contrast below its limit: {low}; not read: {unread}");
}

fn depth(w: &gtk::Widget, root: &gtk::Widget) -> usize {
    let mut n = 0;
    let mut p = w.parent();
    while let Some(x) = p {
        n += 1;
        if &x == root {
            break;
        }
        p = x.parent();
    }
    n
}

fn describe(w: &gtk::Widget) -> String {
    if let Some(l) = w.downcast_ref::<gtk::Label>() {
        return format!("text \"{}\"", l.text());
    }
    if let Some(b) = w.downcast_ref::<gtk::Button>() {
        return format!("label {:?}", b.label().map(|s| s.to_string()));
    }
    String::new()
}

type Rgb = (f64, f64, f64);

fn luminance((r, g, b): Rgb) -> f64 {
    let f = |c: f64| if c <= 0.03928 { c / 12.92 } else { ((c + 0.055) / 1.055).powf(2.4) };
    0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
}

fn contrast(a: Rgb, b: Rgb) -> f64 {
    let (la, lb) = (luminance(a), luminance(b));
    (la.max(lb) + 0.05) / (la.min(lb) + 0.05)
}

#[derive(Default)]
struct Seen {
    text: Vec<Rgb>,
    background: Vec<Rgb>,
    border: Vec<Rgb>,
}

/// The render nodes of a widget, read as text (gsk_render_node_serialize): the
/// colors of its text nodes, and of its color nodes and gradients.
fn nodes(widget: &gtk::Widget) -> Seen {
    let mut seen = Seen::default();
    let paintable = gtk::WidgetPaintable::new(Some(widget));
    let snapshot = gtk::Snapshot::new();
    paintable.snapshot(
        &snapshot,
        paintable.intrinsic_width() as f64,
        paintable.intrinsic_height() as f64,
    );
    let Some(node) = snapshot.to_node() else { return seen };
    let bytes = node.serialize();
    let text = String::from_utf8_lossy(&bytes);
    if std::env::var_os("VT017_RAW").is_some() && widget.is::<gtk::Button>() {
        println!("render nodes of {}:\n{text}", widget.type_().name());
    }
    let mut kind = String::new();
    for line in text.lines() {
        let line = line.trim();
        if let Some(name) = line.strip_suffix('{') {
            kind = name.rsplit(':').next().unwrap_or("").trim().to_string();
        }
        let wants_color = line.starts_with("color:") || line.starts_with("colors:") || line.starts_with("stops:");
        if !wants_color && kind != "color" {
            continue;
        }
        if !["text", "color", "linear-gradient", "border"].contains(&kind.as_str()) {
            continue;
        }
        let mut rest = line;
        while let Some(i) = rest.find("rgb") {
            rest = &rest[i + 3..];
            // a color is "rgb(" or "rgba(": the same letters stand in other
            // places of the text too (names of color spaces, data of images)
            let Some(arguments) = rest.strip_prefix('a').unwrap_or(rest).strip_prefix('(') else { continue };
            let Some(close) = arguments.find(')') else { break };
            let parts: Vec<f64> = arguments[..close]
                .split(',')
                .filter_map(|p| p.trim().parse().ok())
                .collect();
            if parts.len() >= 3 {
                let c = (parts[0] / 255.0, parts[1] / 255.0, parts[2] / 255.0);
                match kind.as_str() {
                    "text" => seen.text.push(c),
                    "border" => seen.border.push(c),
                    _ => seen.background.push(c),
                }
            }
            rest = &arguments[close..];
        }
    }
    seen
}

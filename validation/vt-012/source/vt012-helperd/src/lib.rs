//! VT-012: what the helper and the client of the tests share. The grammar is
//! validation/vt-012/grammar.md. A prototype of a validation task; it never
//! becomes a component of the product.

pub mod channel;
pub mod grammar;

#[cfg(test)]
mod tests;

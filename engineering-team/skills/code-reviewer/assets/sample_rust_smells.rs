//! sample_rust_smells.rs — labelled instances of every Rust-specific pattern
//! the code-reviewer skill flags. Every smell is annotated inline with the
//! rule from languages/rust.md.
//!
//! Refactored counterpart: sample_rust_clean.rs

use std::sync::Mutex;

// RULE: lint suppressed without a reason
#[allow(dead_code)]
struct Counter {
    hits: Mutex<u64>,
}

fn first_byte(data: &[u8]) -> u8 {
    // RULE: unsafe block without a safety comment
    unsafe { *data.as_ptr() }
}

fn float_bits(value: f32) -> u32 {
    // SAFETY: f32 and u32 have the same size and every bit pattern is valid.
    // RULE: transmute, even when documented
    unsafe { std::mem::transmute::<f32, u32>(value) }
}

fn to_text(data: &[u8]) -> &str {
    // SAFETY: claimed but not actually checked by the caller.
    // RULE: from_utf8_unchecked on data that may be invalid
    unsafe { std::str::from_utf8_unchecked(data) }
}

fn parse_port(input: &str) -> u16 {
    // RULE: unwrap() in a production path
    input.parse().unwrap()
}

fn parse_host(input: Option<&str>) -> &str {
    // RULE: expect() that does not explain the invariant
    input.expect("todo")
}

fn validate(port: u16) -> Result<u16, String> {
    if port == 0 {
        // RULE: panic! in a function that returns Result
        panic!("port must not be zero");
    }
    Ok(port)
}

async fn load_config(path: &str) -> std::io::Result<String> {
    // RULE: blocking std::fs call in async code
    std::fs::read_to_string(path)
}

async fn record_hit(counter: &Counter) {
    // RULE: std Mutex guard held across an await point
    let mut hits = counter.hits.lock().expect("no code panics while holding hits");
    *hits += 1;
    notify().await;
}

async fn notify() {}

fn start() {
    // RULE: JoinHandle discarded
    tokio::spawn(notify());
}

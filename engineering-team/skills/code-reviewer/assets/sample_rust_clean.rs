//! sample_rust_clean.rs — sample_rust_smells.rs refactored per
//! rules/universal.md + languages/rust.md. Same surface area, zero
//! detector hits.

use std::sync::Mutex;

#[allow(dead_code, reason = "constructed by the embedding application")]
struct Counter {
    hits: Mutex<u64>,
}

fn first_byte(data: &[u8]) -> Option<u8> {
    if data.is_empty() {
        return None;
    }
    // SAFETY: data is non-empty, so its pointer is valid for one read.
    Some(unsafe { *data.as_ptr() })
}

fn float_bits(value: f32) -> u32 {
    // Safe, dedicated conversion instead of transmute
    value.to_bits()
}

fn to_text(data: &[u8]) -> Result<&str, std::str::Utf8Error> {
    std::str::from_utf8(data)
}

fn parse_port(input: &str) -> Result<u16, std::num::ParseIntError> {
    // The caller decides what an invalid port means
    input.parse()
}

fn parse_host(input: Option<&str>) -> &str {
    input.expect("clap guarantees --host is present")
}

fn validate(port: u16) -> Result<u16, String> {
    if port == 0 {
        return Err("port must not be zero".to_string());
    }
    Ok(port)
}

async fn load_config(path: &str) -> std::io::Result<String> {
    // Async equivalent of std::fs::read_to_string
    tokio::fs::read_to_string(path).await
}

async fn record_hit(counter: &Counter) {
    {
        let mut hits = counter.hits.lock().expect("no code panics while holding hits");
        *hits += 1;
    }
    // The guard is dropped before the await point
    notify().await;
}

async fn notify() {}

async fn start() {
    let handle = tokio::spawn(notify());
    if let Err(error) = handle.await {
        eprintln!("notify task failed: {error}");
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_a_port() {
        // unwrap() is idiomatic in tests
        assert_eq!(parse_port("80").unwrap(), 80);
    }
}

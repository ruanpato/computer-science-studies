fn greeting(name: &str) -> String {
    format!("hello from {name}")
}

fn main() {
    println!("{}", greeting("Rust"));
}

#[cfg(test)]
mod tests {
    use super::greeting;

    #[test]
    fn greets_by_name() {
        assert_eq!(greeting("Rust"), "hello from Rust");
    }
}

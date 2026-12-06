pub fn shout(s: String) -> String {
    let n = s.len();
    format!("{}{}", s.to_lowercase(), n)
}

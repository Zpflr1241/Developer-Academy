/// 문자열을 대문자로 바꾸고 원래 길이(바이트)를 뒤에 붙인다.
pub fn shout(s: String) -> String {
    let n = s.len();
    let moved = s;
    format!("{}{}", moved.to_uppercase(), n)
}

/// 문자열을 대문자로 바꾸고 원래 길이(바이트)를 뒤에 붙인다.
pub fn shout(s: String) -> String {
    let moved = s;
    let n = s.len();
    format!("{}{}", moved.to_uppercase(), n)
}

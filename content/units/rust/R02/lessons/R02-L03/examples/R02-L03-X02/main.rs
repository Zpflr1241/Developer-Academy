fn main() {
    // 실수 -> 정수: 소수부를 버리고(0 방향), 범위를 벗어나면 끝값으로 포화한다
    println!("3.99 as i32 = {}", 3.99f64 as i32);
    println!("-3.99 as i32 = {}", -3.99f64 as i32);
    println!("1e20 as i32 = {}", 1e20f64 as i32);
    println!("-1e20 as i32 = {}", -1e20f64 as i32);
    println!("-5.0 as u8 = {}", -5.0f64 as u8);
    println!("NaN as i32 = {}", f64::NAN as i32);

    // 정수 -> 실수: 가수부가 모자라면 가장 가까운 값으로 반올림된다
    println!("16777217 as f32 = {}", 16777217i32 as f32);
    println!("16777217 as f64 = {}", 16777217i32 as f64);

    // u8 -> char, char -> 정수
    println!("65u8 as char = {}", 65u8 as char);
    println!("'A' as u32 = {}", 'A' as u32);
    println!("'가' as u32 = {}", '가' as u32);
    println!("'가' as u8 = {}", '가' as u8);
}

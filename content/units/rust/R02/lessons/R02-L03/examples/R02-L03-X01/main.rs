fn main() {
    let wide: i32 = 300;
    let minus_one: i32 = -1;
    let small_neg: i8 = -56;
    let byte: u8 = 200;
    let big: i32 = 70000;

    // 큰 정수 -> 작은 정수: 하위 비트만 남긴다
    println!("300i32 as u8 = {} ({:08b})", wide as u8, wide as u8);
    println!("70000i32 as i16 = {}", big as i16);

    // 같은 크기의 부호 전환: 비트는 그대로, 해석만 바뀐다
    println!("-1i32 as u32 = {}", minus_one as u32);
    println!("200u8 as i8 = {}", byte as i8);
    println!("-56i8 as u8 = {} ({:08b})", small_neg as u8, small_neg as u8);

    // 작은 정수 -> 큰 정수: 부호 있으면 부호 확장, 없으면 0 확장
    println!("-56i8 as i32 = {}", small_neg as i32);
    println!("{:032b}", small_neg as i32);
    println!("200u8 as i32 = {}", byte as i32);
    println!("{:032b}", byte as i32);
    println!("-56i8 as u32 = {}", small_neg as u32);
}

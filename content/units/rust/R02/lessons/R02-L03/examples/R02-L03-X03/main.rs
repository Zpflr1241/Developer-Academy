fn main() {
    let top: u8 = u8::MAX;

    // 래핑: 2의 보수 순환을 의도적으로 사용한다
    println!("255 wrapping_add 1 = {}", top.wrapping_add(1));
    println!("0 wrapping_sub 1 = {}", 0u8.wrapping_sub(1));
    println!("100 wrapping_mul 3 = {}", 100u8.wrapping_mul(3));

    // 포화: 범위의 끝에서 멈춘다
    println!("255 saturating_add 10 = {}", top.saturating_add(10));
    println!("5 saturating_sub 10 = {}", 5u8.saturating_sub(10));

    // overflowing: (래핑된 값, 넘쳤는지)
    println!("{:?}", top.overflowing_add(1));
    println!("{:?}", 10u8.overflowing_add(1));

    // checked: 값이 있으면 Some(값), 없으면 None (Option은 R07)
    println!("{:?}", top.checked_add(1));
    println!("{:?}", 10u8.checked_add(1));

    // 부호 없는 두 수의 거리
    println!("abs_diff = {}", 3u32.abs_diff(10));
    println!("abs_diff = {}", 10u32.abs_diff(3));
}

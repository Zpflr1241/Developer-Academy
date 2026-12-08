fn main() {
    // 정수 나눗셈은 0 방향으로 절단하고, 나머지의 부호는 나뉘는 수를 따른다
    println!("7 / 2 = {}, -7 / 2 = {}", 7 / 2, -7 / 2);
    println!("7 % 3 = {}, -7 % 3 = {}", 7 % 3, -7 % 3);
    println!("rem_euclid: {}", (-7i32).rem_euclid(3));

    // 올림 나눗셈
    let size: u32 = 1025;
    let unit: u32 = 1024;
    println!("관용구: {}", (size + unit - 1) / unit);
    println!("div_ceil: {}", size.div_ceil(unit));
    println!("딱 나누어떨어질 때: {}", 2048u32.div_ceil(unit));

    // 부동소수점 비교
    let sum = 0.1f64 + 0.2f64;
    println!("0.1 + 0.2 = {}", sum);
    println!("== 0.3 ? {}", sum == 0.3);
    println!("허용 오차 비교: {}", (sum - 0.3).abs() < 1e-9);

    let nan = f64::NAN;
    println!("NaN == NaN ? {}", nan == nan);
    println!("NaN < 1.0 ? {}, NaN > 1.0 ? {}", nan < 1.0, nan > 1.0);
    println!("is_nan: {}", nan.is_nan());
}

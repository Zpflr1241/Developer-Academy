/// 바이트 수를 KiB(1024바이트) 단위로 올림해 돌려준다.
pub fn kib_ceil(bytes: u64) -> u64 {
    (bytes + 1023) / 1024
}

/// 섭씨 온도를 화씨 온도로 바꾼다.
pub fn celsius_to_fahrenheit(celsius: f64) -> f64 {
    celsius * (9 / 5) as f64 + 32.0
}

/// 0 이상의 실수를 가장 가까운 정수로 반올림한다(.5는 올림).
pub fn round_half_up(x: f64) -> i64 {
    (x + 0.5) as i64
}

/// 두 정수의 평균을 실수로 돌려준다.
pub fn average_as_f64(a: i32, b: i32) -> f64 {
    (a as f64 + b as f64) / 2.0
}

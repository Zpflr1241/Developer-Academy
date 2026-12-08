use exercise::{average_as_f64, celsius_to_fahrenheit, kib_ceil, round_half_up};

fn close(actual: f64, expected: f64) -> bool {
    (actual - expected).abs() < 1e-9
}

/// 0바이트는 0KiB이고 정확히 1024의 배수이면 올리지 않는다
#[test]
fn kib_ceil_exact_multiples_do_not_round_up() {
    assert_eq!(kib_ceil(0), 0);
    assert_eq!(kib_ceil(1024), 1);
    assert_eq!(kib_ceil(2048), 2);
    assert_eq!(kib_ceil(1_048_576), 1024);
}

/// 배수보다 1바이트 모자라거나 넘으면 경계에서 올림이 갈린다
#[test]
fn kib_ceil_one_byte_around_boundary() {
    assert_eq!(kib_ceil(1023), 1);
    assert_eq!(kib_ceil(2049), 3);
}

/// 10^18 바이트 근처에서도 정확하다
#[test]
fn kib_ceil_handles_huge_sizes() {
    assert_eq!(kib_ceil(1_000_000_000_000_000_000), 976_562_500_000_000);
    assert_eq!(kib_ceil(999_999_999_999_999_999), 976_562_500_000_000);
}

/// 소수가 있는 섭씨 온도도 허용 오차 안에서 맞는다
#[test]
fn celsius_to_fahrenheit_fractional_and_negative() {
    assert!(close(celsius_to_fahrenheit(36.6), 97.88), "36.6도는 97.88도");
    assert!(close(celsius_to_fahrenheit(-273.15), -459.67), "-273.15도는 -459.67도");
}

/// 소수부가 정확히 0.5이면 올리고 0이면 그대로다
#[test]
fn round_half_up_boundaries() {
    assert_eq!(round_half_up(0.0), 0);
    assert_eq!(round_half_up(0.25), 0);
    assert_eq!(round_half_up(0.5), 1);
    assert_eq!(round_half_up(0.75), 1);
    assert_eq!(round_half_up(7.0), 7);
}

/// 큰 값도 정수로 정확히 바뀐다
#[test]
fn round_half_up_large_values() {
    assert_eq!(round_half_up(1_234_567.5), 1_234_568);
    assert_eq!(round_half_up(1_000_000_000_000.0), 1_000_000_000_000);
}

/// 음수가 섞여도 평균의 부호와 소수부가 맞는다
#[test]
fn average_with_negative_values() {
    assert!(close(average_as_f64(-3, 0), -1.5), "(-3, 0)의 평균은 -1.5");
    assert!(close(average_as_f64(-7, 2), -2.5), "(-7, 2)의 평균은 -2.5");
    assert!(close(average_as_f64(5, 5), 5.0), "같은 두 수의 평균은 그 수");
}

/// 두 값의 합이 i32 범위를 넘어도 panic 없이 정확하다
#[test]
fn average_does_not_overflow_i32() {
    assert!(close(average_as_f64(i32::MAX, i32::MAX), 2147483647.0), "MAX와 MAX의 평균");
    assert!(close(average_as_f64(i32::MIN, i32::MIN), -2147483648.0), "MIN과 MIN의 평균");
    assert!(close(average_as_f64(i32::MIN, i32::MAX), -0.5), "MIN과 MAX의 평균");
}

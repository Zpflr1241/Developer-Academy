use exercise::{average_as_f64, celsius_to_fahrenheit, kib_ceil, round_half_up};

fn close(actual: f64, expected: f64) -> bool {
    (actual - expected).abs() < 1e-9
}

/// 1024바이트로 나누어떨어지지 않으면 KiB 수를 올린다
#[test]
fn kib_ceil_rounds_partial_kib_up() {
    assert_eq!(kib_ceil(1), 1);
    assert_eq!(kib_ceil(1025), 2);
    assert_eq!(kib_ceil(5000), 5);
}

/// 섭씨를 화씨로 바꾼다
#[test]
fn celsius_to_fahrenheit_known_points() {
    assert!(close(celsius_to_fahrenheit(0.0), 32.0), "0도는 32도");
    assert!(close(celsius_to_fahrenheit(100.0), 212.0), "100도는 212도");
    assert!(close(celsius_to_fahrenheit(-40.0), -40.0), "-40도는 -40도");
}

/// 소수부가 0.5 미만이면 내리고 0.5 이상이면 올린다
#[test]
fn round_half_up_rounds_to_nearest() {
    assert_eq!(round_half_up(2.4), 2);
    assert_eq!(round_half_up(2.6), 3);
}

/// 평균의 소수부를 버리지 않는다
#[test]
fn average_keeps_fraction() {
    assert!(close(average_as_f64(1, 2), 1.5), "(1, 2)의 평균은 1.5");
    assert!(close(average_as_f64(10, 20), 15.0), "(10, 20)의 평균은 15.0");
}

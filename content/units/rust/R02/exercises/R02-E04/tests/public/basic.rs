use exercise::{apply_discounts, average_per_item, boxes_needed};

/// 10%를 먼저 할인한 뒤 쿠폰 500원을 뺀다
#[test]
fn discount_rate_then_coupon() {
    assert_eq!(apply_discounts(10000), 8500);
    assert_eq!(apply_discounts(4000), 3100);
}

/// 평균은 전체 점수를 항목 수로 나눈 몫이다
#[test]
fn average_is_total_divided_by_count() {
    let count: u8 = 4;
    assert_eq!(average_per_item(100, count), 25);
    let count: u8 = 3;
    assert_eq!(average_per_item(10, count), 3);
}

/// 남는 물건이 있으면 상자가 하나 더 필요하다
#[test]
fn boxes_round_up() {
    assert_eq!(boxes_needed(10, 3), 4);
    assert_eq!(boxes_needed(9, 3), 3);
}

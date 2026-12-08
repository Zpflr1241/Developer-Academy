use exercise::{apply_discounts, average_per_item, boxes_needed};

/// 쿠폰을 빼면 0원 아래가 되는 금액은 0원이 된다
#[test]
fn discount_never_goes_below_zero() {
    assert_eq!(apply_discounts(0), 0);
    assert_eq!(apply_discounts(400), 0);
    assert_eq!(apply_discounts(555), 0);
    assert_eq!(apply_discounts(556), 1);
}

/// 할인율을 먼저 적용하고 쿠폰은 그 뒤에 뺀다
#[test]
fn discount_order_matters() {
    assert_eq!(apply_discounts(5555), 4500);
    assert_eq!(apply_discounts(1000), 400);
}

/// u32 범위 끝 근처의 금액도 정확하다
#[test]
fn discount_with_large_price() {
    assert_eq!(apply_discounts(4_000_000_000), 3_599_999_500);
}

/// 점수 합이 255를 넘어도 평균이 잘리지 않는다
#[test]
fn average_with_large_total() {
    let count: u8 = 4;
    assert_eq!(average_per_item(1000, count), 250);
    let count: u8 = 255;
    assert_eq!(average_per_item(4_000_000_000, count), 15_686_274);
}

/// 항목이 하나이거나 점수 합이 0이어도 맞다
#[test]
fn average_with_single_item_and_zero_total() {
    let count: u8 = 1;
    assert_eq!(average_per_item(7, count), 7);
    let count: u8 = 5;
    assert_eq!(average_per_item(0, count), 0);
}

/// 정확히 나누어떨어지면 올리지 않고 물건이 없으면 상자도 없다
#[test]
fn boxes_exact_multiples_and_zero_items() {
    assert_eq!(boxes_needed(0, 5), 0);
    assert_eq!(boxes_needed(5, 5), 1);
    assert_eq!(boxes_needed(6, 5), 2);
}

/// 상자 하나에 1개씩이거나 상자가 아주 클 때도 맞다
#[test]
fn boxes_extreme_sizes() {
    assert_eq!(boxes_needed(1_000_000_000, 1), 1_000_000_000);
    assert_eq!(boxes_needed(1, 1_000_000_000), 1);
    assert_eq!(boxes_needed(1_000_000_000, 1_000_000_000), 1);
}

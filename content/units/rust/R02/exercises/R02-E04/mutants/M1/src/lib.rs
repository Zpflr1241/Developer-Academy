/// 정가에서 10%를 내림 계산으로 할인하고, 그다음 쿠폰 500원을 뺀 금액을 돌려준다.
/// 금액은 0원 아래로 내려가지 않는다.
pub fn apply_discounts(price: u32) -> u32 {
    let current = price;
    let after_rate = current - current / 10;
    let after_coupon = after_rate.saturating_sub(500);
    current
}

/// 전체 점수를 항목 수로 나눈 평균(소수부 버림)을 돌려준다. 항목 수는 1 이상이다.
pub fn average_per_item(total: u32, count: u8) -> u32 {
    total / count as u32
}

/// 물건을 상자에 나누어 담을 때 필요한 상자 수(올림)를 돌려준다. 상자 하나에 들어가는 개수는 1 이상이다.
pub fn boxes_needed(items: u32, per_box: u32) -> u32 {
    (items + per_box - 1) / per_box
}

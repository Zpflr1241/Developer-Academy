/// 택배 무게(단위 100g, 0~255)를 요금 구간 코드로 바꾼다.
pub fn weight_class(weight: u8) -> u8 {
    match weight {
        0..=9 => 1,
        10..=49 => 2,
        50..=199 => 3,
        200..=255 => 4,
    }
}

/// 건널목에서 차량과 보행자의 유무로 신호 코드를 정한다.
pub fn lane_signal(car: bool, pedestrian: bool) -> u8 {
    match (car, pedestrian) {
        (false, false) => 0,
        (true, false) => 1,
        (false, true) => 2,
        (true, true) => 3,
    }
}

/// 점수 합계와 응시 인원으로 평균 점수를 구한다. 응시 인원이 0이면 0.0이다.
pub fn average_score(total: u32, count: u32) -> f64 {
    if count == 0 {
        0.0
    } else {
        total as f64 / count as f64
    }
}

/// 계수기를 `step`만큼 올린다. 결과는 `limit`을 넘지 않는다. (`value`는 `limit` 이하)
/// 예: (98, 5, 100) -> 100
pub fn bump_counter(value: u8, step: u8, limit: u8) -> u8 {
    todo!("구현하세요")
}

/// 계수기를 `step`만큼 내린다. 결과는 0 아래로 내려가지 않는다.
/// 예: (3, 10) -> 0
pub fn drop_counter(value: u8, step: u8) -> u8 {
    todo!("구현하세요")
}

/// 시퀀스 번호의 다음 값을 돌려준다. 65535 다음은 0이다.
pub fn next_seq(seq: u16) -> u16 {
    todo!("구현하세요")
}

/// `from`에서 앞으로 몇 칸 가면 `to`에 도달하는지 돌려준다. 65535 다음은 0으로 순환한다.
/// 예: (65535, 0) -> 1
pub fn seq_distance(from: u16, to: u16) -> u16 {
    todo!("구현하세요")
}

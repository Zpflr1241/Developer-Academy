/// 총 초를 (시, 분, 초) 튜플로 분해한다.
pub fn split_seconds(total: u64) -> (u64, u8, u8) {
    let hours = total / 3600;
    let minutes = (total / 60 % 60) as u8;
    let seconds = (total % 60) as u8;
    (hours, minutes, seconds)
}

/// (시, 분, 초) 튜플을 총 초로 합친다.
pub fn join_seconds(hms: (u64, u8, u8)) -> u64 {
    let (hours, minutes, seconds) = hms;
    hours * 3600 + (minutes * 60) as u64 + seconds as u64
}

/// 두 시각(길이)을 더해 올림이 반영된 (시, 분, 초)로 돌려준다.
pub fn add_times(a: (u64, u8, u8), b: (u64, u8, u8)) -> (u64, u8, u8) {
    split_seconds(join_seconds(a) + join_seconds(b))
}

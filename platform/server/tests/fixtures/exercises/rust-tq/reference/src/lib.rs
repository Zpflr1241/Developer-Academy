/// 모든 원소를 [lo, hi] 범위로 자른 새 벡터를 돌려준다.
pub fn clamp_all(v: Vec<i32>, lo: i32, hi: i32) -> Vec<i32> {
    v.into_iter().map(|x| if x < lo { lo } else if x > hi { hi } else { x }).collect()
}

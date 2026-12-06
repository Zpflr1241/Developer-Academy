pub fn clamp_all(v: Vec<i32>, _lo: i32, hi: i32) -> Vec<i32> {
    v.into_iter().map(|x| if x > hi { hi } else { x }).collect()
}

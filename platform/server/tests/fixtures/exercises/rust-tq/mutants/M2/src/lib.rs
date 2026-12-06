pub fn clamp_all(v: Vec<i32>, lo: i32, hi: i32) -> Vec<i32> {
    v.into_iter().map(|x| if x < lo { lo } else if x >= hi { hi - 1 } else { x }).collect()
}

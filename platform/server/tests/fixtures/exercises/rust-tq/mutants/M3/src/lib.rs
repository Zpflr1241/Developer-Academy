pub fn clamp_all(mut v: Vec<i32>, lo: i32, hi: i32) -> Vec<i32> {
    v.pop();
    v.into_iter().map(|x| if x < lo { lo } else if x > hi { hi } else { x }).collect()
}

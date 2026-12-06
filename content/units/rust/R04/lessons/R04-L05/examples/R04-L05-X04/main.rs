// 합계만 계산하면 되는데 벡터의 소유권을 받아 버리는 함수
fn summarize(scores: Vec<u32>) -> u32 {
    let mut sum = 0;
    for s in scores {
        sum += s;
    }
    sum
}

fn main() {
    let scores = vec![90, 75, 88];
    let total = summarize(scores);
    let count = scores.len();
    println!("합계 {}, 개수 {}", total, count);
}

fn main() {
    let data = [5, 8, 13, 21];
    let mut sum = 0;
    // 0..=4 의 마지막 값 4는 배열의 유효 인덱스(0..=3)를 벗어난다
    for i in 0..=4 {
        println!("i={i}");
        sum += data[i];
    }
    println!("sum={sum}");
}

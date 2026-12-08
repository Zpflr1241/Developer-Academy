// 반박 가능한 패턴을 if let 과 let else 에서 쓰는 모습을 미리 본다.
// Option 과 함께 쓰는 본격적인 형태는 R07 에서 다룬다.
fn second_after_one(arr: [i32; 3]) -> i32 {
    // 패턴이 맞지 않으면 else 블록이 실행되고, 그 블록은 함수를 벗어나야 한다
    let [1, second, _] = arr else {
        return -1;
    };
    second
}

fn main() {
    let pair = (0, 7);
    if let (0, y) = pair {
        println!("첫 값이 0이다. y={y}");
    } else {
        println!("일치하지 않는다: {pair:?}");
    }

    let other = (2, 7);
    if let (0, y) = other {
        println!("첫 값이 0이다. y={y}");
    } else {
        println!("일치하지 않는다: {other:?}");
    }

    println!("{}", second_after_one([1, 9, 3]));
    println!("{}", second_after_one([2, 9, 3]));
}

fn main() {
    // 섀도잉은 타입까지 바꿀 수 있다: 같은 이름이 문자열에서 정수로 바뀐다
    let width = "    ";
    println!("문자열: [{}]", width);
    let width = width.len();
    println!("정수: {}", width);
    let width = width * 2;
    println!("두 배: {}", width);

    // 블록 안의 섀도잉은 블록이 끝나면 사라진다
    let x = 5;
    {
        let x = x * 10;
        println!("안쪽 x = {}", x);
        {
            let x = "가장 안쪽";
            println!("가장 안쪽 x = {}", x);
        }
        println!("안쪽 x = {}", x);
    }
    println!("바깥 x = {}", x);

    // mut로 같은 변수를 바꾸는 것은 블록 밖에서도 보인다
    let mut y = 1;
    {
        y += 1;
    }
    println!("y = {}", y);
}

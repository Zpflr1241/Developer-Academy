// 구조체와 derive 문법은 R06에서 자세히 다룬다. 여기서는 주어진 형태를 그대로 읽는다.
#[derive(Clone, Copy)]
struct Point {
    x: i32,
    y: i32,
}

#[derive(Clone)]
struct Label {
    text: String,
}

fn main() {
    // Copy 타입: 대입하면 독립된 사본이 생기고 원본도 그대로 쓸 수 있다
    let p = Point { x: 1, y: 2 };
    let mut q = p;
    q.x = 10;
    println!("p = ({}, {}), q = ({}, {})", p.x, p.y, q.x, q.y);

    // Copy가 아닌 타입: 사본이 필요하면 clone을 명시한다
    let a = Label { text: String::from("원본") };
    let mut b = a.clone();
    b.text.push_str(" 수정");
    println!("a = {}, b = {}", a.text, b.text);
    println!("서로 다른 힙 버퍼인가: {}", a.text.as_ptr() != b.text.as_ptr());
}

// 구조체 문법은 R06에서 자세히 다룬다. 여기서는 주어진 형태를 그대로 읽는다.
// Node 안에 Node가 직접 들어 있다: 크기를 계산하려면 자기 자신의 크기가 필요하다.
struct Node {
    value: i32,
    next: Node,
}

fn main() {
    println!("{}", std::mem::size_of::<Node>());
}

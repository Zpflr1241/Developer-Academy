// Tracer는 해제될 때 자기 이름을 출력한다 (구조체·impl 문법은 R06에서 다룬다)
struct Tracer {
    label: char,
}

impl Drop for Tracer {
    fn drop(&mut self) {
        println!("  drop: {}", self.label);
    }
}

// 인자로 받은 값을 돌려주지 않는다: 해제 책임이 이 함수에서 끝난다
fn consume(t: Tracer) {
    println!("consume 안: {}", t.label);
}

// 인자로 받은 값을 그대로 반환한다: 소유권이 호출자에게 돌아간다
fn pass_through(t: Tracer) -> Tracer {
    println!("pass_through 안: {}", t.label);
    t
}

fn main() {
    let a = Tracer { label: 'a' };
    let b = Tracer { label: 'b' };

    consume(a);
    println!("consume 호출 뒤");

    let c = pass_through(b);
    println!("pass_through 호출 뒤: {}", c.label);
    println!("main 끝");
}

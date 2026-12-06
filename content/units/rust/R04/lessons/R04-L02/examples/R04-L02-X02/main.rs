// Tracer는 해제될 때 자기 이름을 출력한다 (구조체·impl 문법은 R06에서 다룬다)
struct Tracer {
    label: char,
}

impl Drop for Tracer {
    fn drop(&mut self) {
        println!("  drop: {}", self.label);
    }
}

fn main() {
    let a = Tracer { label: 'a' };
    let b = Tracer { label: 'b' };
    let c = Tracer { label: 'c' };
    println!("선언 순서: {} {} {}", a.label, b.label, c.label);

    // 재대입: 변수에 들어 있던 이전 값은 대입 시점에 바로 해제된다
    let mut slot = Tracer { label: 'x' };
    println!("slot = {}, 이제 y를 대입한다", slot.label);
    slot = Tracer { label: 'y' };
    println!("대입 직후 slot = {}", slot.label);

    // 섀도잉: 이전 변수는 이름만 가려질 뿐 스코프 끝까지 살아 있다
    let shadow = Tracer { label: 's' };
    println!("첫 shadow = {}", shadow.label);
    let shadow = Tracer { label: 't' };
    println!("둘째 shadow = {}", shadow.label);

    println!("main 끝");
}

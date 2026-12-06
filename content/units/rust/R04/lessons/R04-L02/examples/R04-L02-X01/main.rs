// 구조체와 impl 문법은 R06, drop의 &mut self는 R05에서 다룬다.
// 여기서는 "해제될 때 자기 이름을 출력하는 타입"으로 그대로 읽는다.
struct Tracer {
    label: char,
}

impl Drop for Tracer {
    fn drop(&mut self) {
        println!("  drop: {}", self.label);
    }
}

fn work() {
    let temp = Tracer { label: 'w' };
    println!("work 실행 중: {}", temp.label);
} // temp의 스코프가 여기서 끝난다

fn main() {
    println!("main 시작");
    let outer = Tracer { label: 'o' };
    {
        let inner = Tracer { label: 'i' };
        println!("내부 블록 끝 직전: {}", inner.label);
    } // inner의 스코프 끝
    println!("내부 블록 다음 줄");
    work();
    println!("work 호출 다음 줄");
    println!("main 끝 직전: {}", outer.label);
} // outer의 스코프 끝

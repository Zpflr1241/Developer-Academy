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
    let first = Tracer { label: '1' };
    let second = Tracer { label: '2' };

    // drop 함수로 스코프 끝을 기다리지 않고 바로 해제한다
    drop(first);
    println!("first를 직접 해제한 뒤, second = {}", second.label);

    // 튜플의 원소는 앞에서부터 차례로 해제된다
    let _pair = (Tracer { label: 'p' }, Tracer { label: 'q' });

    // _ 패턴은 값을 어떤 이름에도 묶지 않는다: 새로 만든 값은 그 문장이 끝나자마자 해제된다
    let _ = Tracer { label: 'u' };
    println!("let _ 다음 줄");

    // _keep처럼 밑줄로 시작하는 이름은 보통 변수와 같이 스코프 끝까지 산다
    let _keep = Tracer { label: 'k' };
    println!("main 끝");
}

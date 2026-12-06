struct Tracer {
    label: char,
}

impl Drop for Tracer {
    fn drop(&mut self) {
        println!("drop: {}", self.label);
    }
}

fn main() {
    let t = Tracer { label: 'a' };
    drop(t); // 소유권이 drop 함수로 넘어가고 그 안에서 해제된다
    println!("해제한 값의 이름: {}", t.label);
}

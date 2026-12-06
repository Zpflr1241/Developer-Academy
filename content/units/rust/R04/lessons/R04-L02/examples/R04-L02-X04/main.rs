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
    // drop 메서드를 직접 호출하면 스코프 끝에서 한 번 더 호출될 것이다
    t.drop();
    println!("끝");
}

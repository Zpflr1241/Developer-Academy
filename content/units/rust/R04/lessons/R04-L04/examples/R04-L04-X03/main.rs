// 구조체·impl 문법은 R06, &self와 &mut self는 R05에서 다룬다. 주어진 형태를 그대로 읽는다.
struct Buffer {
    label: char,
    data: Vec<u8>,
}

// clone이 호출될 때마다 무슨 일이 일어나는지 출력하도록 직접 구현한다
impl Clone for Buffer {
    fn clone(&self) -> Buffer {
        println!("  clone 실행: {} ({}바이트 복사)", self.label, self.data.len());
        Buffer {
            label: self.label.to_ascii_uppercase(),
            data: self.data.clone(),
        }
    }
}

impl Drop for Buffer {
    fn drop(&mut self) {
        println!("  drop: {}", self.label);
    }
}

fn main() {
    let a = Buffer { label: 'a', data: vec![0; 4096] };
    println!("1) a.clone() 호출");
    let b = a.clone();
    println!("2) let c = a; (Move: 아무 코드도 실행되지 않는다)");
    let c = a;
    println!("3) b = {}, c = {}", b.label, c.label);
    println!("main 끝");
}

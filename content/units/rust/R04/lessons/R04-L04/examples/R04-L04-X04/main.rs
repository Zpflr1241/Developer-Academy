// 구조체 문법은 R06에서 다룬다. 주어진 형태를 그대로 읽는다.
#[derive(Clone, Copy)]
struct FileHandle {
    id: u32,
}

impl Drop for FileHandle {
    fn drop(&mut self) {
        println!("close {}", self.id);
    }
}

fn main() {
    let h = FileHandle { id: 3 };
    let h2 = h;
    println!("{} {}", h.id, h2.id);
}

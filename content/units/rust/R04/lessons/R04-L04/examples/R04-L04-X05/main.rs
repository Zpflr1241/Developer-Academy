// 구조체 문법은 R06에서 다룬다. 주어진 형태를 그대로 읽는다.
#[derive(Clone, Copy)]
struct User {
    id: u32,
    name: String,
}

fn main() {
    let u = User { id: 1, name: String::from("lee") };
    let v = u;
    println!("{} {} {}", u.id, v.id, v.name);
}

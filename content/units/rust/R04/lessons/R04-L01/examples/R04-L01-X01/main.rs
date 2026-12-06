use std::mem::size_of;

fn main() {
    // 타입만 보고 크기가 정해지는 값들
    println!("{:<18}{:>4} 바이트", "i32", size_of::<i32>());
    println!("{:<18}{:>4} 바이트", "f64", size_of::<f64>());
    println!("{:<18}{:>4} 바이트", "char", size_of::<char>());
    println!("{:<18}{:>4} 바이트", "bool", size_of::<bool>());
    println!("{:<18}{:>4} 바이트", "[i32; 4]", size_of::<[i32; 4]>());
    println!("{:<18}{:>4} 바이트", "[u8; 1000]", size_of::<[u8; 1000]>());

    // 힙 버퍼를 관리하는 타입: 스택에 놓이는 부분의 크기만 센다
    println!("{:<18}{:>4} 바이트", "String", size_of::<String>());
    println!("{:<18}{:>4} 바이트", "Vec<u8>", size_of::<Vec<u8>>());
    println!("{:<18}{:>4} 바이트", "Vec<i64>", size_of::<Vec<i64>>());
    println!("{:<18}{:>4} 바이트", "Box<i32>", size_of::<Box<i32>>());
    println!("{:<18}{:>4} 바이트", "Box<[u8; 1000]>", size_of::<Box<[u8; 1000]>>());
    println!("{:<18}{:>4} 바이트", "usize", size_of::<usize>());

    // 내용이 2바이트든 3000바이트든 String 변수의 크기는 같다
    let short = String::from("hi");
    let long = "가".repeat(1000);
    println!("short.len() = {}, long.len() = {}", short.len(), long.len());
}

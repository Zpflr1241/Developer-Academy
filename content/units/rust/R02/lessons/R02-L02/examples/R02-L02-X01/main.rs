use std::mem::size_of;

fn main() {
    // 정수 타입의 범위는 연관 상수로 확인한다
    println!("i8   {} ~ {}", i8::MIN, i8::MAX);
    println!("u8   {} ~ {}", u8::MIN, u8::MAX);
    println!("i16  {} ~ {}", i16::MIN, i16::MAX);
    println!("i32  {} ~ {}", i32::MIN, i32::MAX);
    println!("u32  {} ~ {}", u32::MIN, u32::MAX);
    println!("i64  {} ~ {}", i64::MIN, i64::MAX);
    println!("u64  0 ~ {}", u64::MAX);
    println!("i128 {} ~ {}", i128::MIN, i128::MAX);
    println!("u128 0 ~ {}", u128::MAX);

    // 크기는 바이트 단위로 확인한다
    println!("i8 {}, i16 {}, i32 {}, i64 {}, i128 {}",
        size_of::<i8>(), size_of::<i16>(), size_of::<i32>(),
        size_of::<i64>(), size_of::<i128>());
    println!("usize {}, isize {}", size_of::<usize>(), size_of::<isize>());
}

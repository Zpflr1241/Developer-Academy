use std::mem::size_of;

fn main() {
    // 정수 리터럴: 접미사, 진법, 밑줄, 바이트 리터럴
    let a = 42;
    let b = 42u8;
    let c = 1_000_000i64;
    let d = 0xff;
    let e = 0o77;
    let f = 0b1010_1010;
    let g = b'A';
    println!("{} {} {} {} {} {} {}", a, b, c, d, e, f, g);

    // 뒤의 사용이 타입을 정한다: h는 u8로 추론되므로 255까지 담을 수 있다
    let h = 255;
    let i: u8 = h;
    println!("{}", i);

    // 정수 나눗셈은 몫만 남기고, 실수 나눗셈은 소수가 남는다
    println!("{} {}", 7 / 2, 7.0 / 2.0);
    println!("{:.3} {}", 1.0f32 / 3.0, 1.0f64 / 3.0);
    println!("f32 {}바이트, f64 {}바이트", size_of::<f32>(), size_of::<f64>());

    // bool과 char
    let ok: bool = 3 > 2;
    let letter = 'z';
    let hangul = '가';
    let emoji = '😀';
    println!("{} {} {} {}", ok, letter, hangul, emoji);
    println!("char {}바이트, bool {}바이트", size_of::<char>(), size_of::<bool>());
    println!("{} {}", hangul.len_utf8(), letter.len_utf8());
    println!("{} {}", hangul as u32, emoji as u32);
}

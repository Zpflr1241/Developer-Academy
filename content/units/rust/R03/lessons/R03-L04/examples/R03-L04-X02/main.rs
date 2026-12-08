// return 은 타입이 ! 이므로 u32 자리에 놓을 수 있다
fn parse_digit(c: char) -> u32 {
    let d: u32 = if c >= '0' && c <= '9' {
        c as u32 - '0' as u32
    } else {
        return 99; // 숫자가 아니면 함수를 여기서 끝낸다. 이 갈래의 타입은 !
    };
    d * 10
}

fn main() {
    println!("{}", parse_digit('7'));
    println!("{}", parse_digit('x'));

    // break 값이 있는 loop 의 타입은 break 값의 타입이다
    let mut n = 1u32;
    let first_big = loop {
        n *= 3;
        if n > 100 {
            break n;
        }
    };
    println!("first_big={first_big}");

    // continue 도 타입이 ! 이므로 match 갈래에 값 대신 쓸 수 있다
    let inputs = ['4', 'a', '6', '?', '9'];
    let mut total = 0;
    let mut i = 0;
    while i < 5 {
        let c = inputs[i];
        i += 1;
        let digit: u32 = match c {
            '0'..='9' => c as u32 - '0' as u32,
            _ => continue,
        };
        total += digit;
    }
    println!("total={total}");
}

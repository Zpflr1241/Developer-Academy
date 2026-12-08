fn main() {
    // rect_area, rect_perimeter, log_line은 main 아래에 정의되어 있어도 호출할 수 있다
    let area = rect_area(6, 4);
    println!("넓이 = {}", area);
    println!("둘레 = {}", rect_perimeter(6, 4));

    // 블록은 표현식이다: 마지막 표현식의 값이 블록의 값이 된다
    let total = {
        let base = 10;
        let bonus = 5;
        (base + bonus) * 2
    };
    println!("블록의 값 = {}", total);

    // 블록 안의 x는 바깥 x를 가리는 새 변수다
    let x = 5;
    let y = {
        let x = x * 2;
        x + 1
    };
    println!("x = {}, y = {}", x, y);

    // 반환 타입이 없는 함수의 값은 ()다
    let nothing = log_line(7);
    println!("log_line의 반환값 = {:?}", nothing);
}

fn rect_area(w: u32, h: u32) -> u32 {
    w * h
}

fn rect_perimeter(w: u32, h: u32) -> u32 {
    let sum = w + h;
    sum * 2
}

fn log_line(code: i32) {
    println!("[log] 코드 {}", code);
}

fn main() {
    // loop는 break 값으로 결과를 돌려준다.
    let mut n = 1;
    let first_over = loop {
        n *= 3;
        if n > 100 {
            break n;
        }
    };
    println!("100을 처음 넘는 3의 거듭제곱: {}", first_over);

    // 레이블 break로 중첩 반복을 한 번에 빠져나온다.
    let grid = [[3, 7, 2], [9, 4, 6], [5, 8, 1]];
    let mut found = (0, 0);
    'outer: for r in 0..3 {
        for c in 0..3 {
            if grid[r][c] == 4 {
                found = (r, c);
                break 'outer;
            }
        }
    }
    println!("4의 위치: {:?}", found);

    // 레이블 continue: 바깥 반복의 다음 차례로 넘어간다.
    let mut rows_with_big = 0;
    'rows: for r in 0..3 {
        for c in 0..3 {
            if grid[r][c] >= 8 {
                rows_with_big += 1;
                continue 'rows;
            }
        }
    }
    println!("8 이상을 가진 행: {}개", rows_with_big);

    // 레이블 붙은 loop에서는 break '레이블 값 으로 결과를 낸다.
    let mut count = 0;
    let pos = 'search: loop {
        for r in 0..3 {
            for c in 0..3 {
                count += 1;
                if grid[r][c] == 6 {
                    break 'search (r, c, count);
                }
            }
        }
        break 'search (9, 9, count);
    };
    println!("6의 위치와 확인한 칸 수: {:?}", pos);
}

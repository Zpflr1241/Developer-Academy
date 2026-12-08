/// `start` 이상인 정수 중에서 `k`의 배수이면서 일의 자리가 `last`인 가장 작은 수를 반환한다.
pub fn first_multiple_ending(start: u32, k: u32, last: u32) -> u32 {
    let mut n = start;
    let mut hits = 0;
    loop {
        if n % k == 0 && n % 10 == last {
            hits += 1;
            if hits == 2 {
                break n;
            }
        }
        n += 1;
    }
}

/// 4x4 격자를 행 우선(0행의 0열부터 오른쪽으로, 다음 행 순서)으로 훑어
/// 값이 `limit`보다 큰 첫 칸의 (행, 열)을 반환한다. 그런 칸이 없으면 (4, 4)를 반환한다.
pub fn find_first_over(grid: [[i32; 4]; 4], limit: i32) -> (usize, usize) {
    let mut found = (4, 4);
    'search: for row in 0..4 {
        for col in 0..4 {
            if grid[row][col] > limit {
                found = (row, col);
                break 'search;
            }
        }
    }
    found
}

use exercise::{find_first_over, first_multiple_ending};

/// 시작값 자신이 조건을 만족하면 시작값을 돌려준다
#[test]
fn first_multiple_ending_start_itself_matches() {
    assert_eq!(first_multiple_ending(63, 7, 3), 63);
    assert_eq!(first_multiple_ending(0, 3, 0), 0);
}

/// 시작값 바로 다음 수부터 찾으면 다음 후보로 넘어간다
#[test]
fn first_multiple_ending_start_just_after_match() {
    assert_eq!(first_multiple_ending(64, 7, 3), 133);
}

/// 11의 배수처럼 후보가 멀리 있는 경우와 큰 시작값에서도 첫 수를 돌려준다
#[test]
fn first_multiple_ending_distant_and_large_start() {
    assert_eq!(first_multiple_ending(1, 11, 0), 110);
    assert_eq!(first_multiple_ending(1_000_000, 13, 7), 1_000_077);
}

/// 행 우선 순서에서 먼저인 칸이 열 우선으로는 나중이어도 행 우선 칸을 고른다
#[test]
fn find_first_over_uses_row_major_order() {
    let grid = [
        [0, 0, 0, 9],
        [9, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ];
    assert_eq!(find_first_over(grid, 5), (0, 3));
}

/// 여러 행에 조건을 만족하는 칸이 있어도 처음 찾은 칸에서 바깥 반복까지 끝낸다
#[test]
fn find_first_over_stops_at_first_match_across_rows() {
    let grid = [
        [0, 0, 7, 8],
        [0, 9, 0, 0],
        [6, 0, 0, 0],
        [0, 0, 0, 5],
    ];
    assert_eq!(find_first_over(grid, 4), (0, 2));
}

/// 가장 첫 칸과 가장 마지막 칸도 찾는다
#[test]
fn find_first_over_first_and_last_cells() {
    let mut first = [[0; 4]; 4];
    first[0][0] = 1;
    assert_eq!(find_first_over(first, 0), (0, 0));

    let mut last = [[0; 4]; 4];
    last[3][3] = 1;
    assert_eq!(find_first_over(last, 0), (3, 3));
}

/// 마지막 열에만 조건을 만족하는 칸이 있어도 찾는다
#[test]
fn find_first_over_only_in_last_column() {
    let mut grid = [[0; 4]; 4];
    grid[2][3] = 8;
    assert_eq!(find_first_over(grid, 7), (2, 3));
}

/// limit과 같은 값은 조건을 만족하지 않는다
#[test]
fn find_first_over_equal_value_is_not_over() {
    let grid = [
        [3, 3, 3, 3],
        [3, 3, 4, 3],
        [3, 3, 3, 3],
        [3, 3, 3, 3],
    ];
    assert_eq!(find_first_over(grid, 3), (1, 2));
}

/// 음수 limit에서도 비교가 정수 순서를 따른다
#[test]
fn find_first_over_negative_limit() {
    let grid = [[-9; 4]; 4];
    assert_eq!(find_first_over(grid, -10), (0, 0));
    assert_eq!(find_first_over(grid, -9), (4, 4));
}

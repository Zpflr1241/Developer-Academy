use exercise::{find_first_over, first_multiple_ending};

/// 시작값 이후 처음으로 조건을 만족하는 수를 찾는다
#[test]
fn first_multiple_ending_finds_first_match() {
    assert_eq!(first_multiple_ending(10, 7, 3), 63, "7의 배수 중 일의 자리가 3인 첫 수");
    assert_eq!(first_multiple_ending(50, 3, 8), 78, "3의 배수 중 일의 자리가 8인 첫 수");
}

/// 값이 limit보다 큰 첫 칸의 좌표를 돌려준다
#[test]
fn find_first_over_returns_coordinate() {
    let grid = [
        [1, 2, 3, 4],
        [5, 6, 20, 8],
        [9, 10, 11, 12],
        [13, 14, 15, 16],
    ];
    assert_eq!(find_first_over(grid, 19), (1, 2));
}

/// 조건을 만족하는 칸이 없으면 (4, 4)를 돌려준다
#[test]
fn find_first_over_without_match_returns_grid_size() {
    let grid = [[0; 4]; 4];
    assert_eq!(find_first_over(grid, 0), (4, 4));
}

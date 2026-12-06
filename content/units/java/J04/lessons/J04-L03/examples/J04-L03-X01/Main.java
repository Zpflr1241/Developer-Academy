public class Main {
    public static void main(String[] args) {
        int[][] grid = new int[2][3];
        grid[1][2] = 5;
        System.out.println("rows = " + grid.length);
        System.out.println("cols = " + grid[0].length);

        // 행마다 길이가 다른 가변 길이 배열
        int[][] tri = new int[4][];
        for (int r = 0; r < tri.length; r++) {
            tri[r] = new int[r + 1];
            for (int c = 0; c < tri[r].length; c++) {
                tri[r][c] = (c == 0 || c == r) ? 1 : tri[r - 1][c - 1] + tri[r - 1][c];
            }
        }
        for (int[] row : tri) {
            StringBuilder sb = new StringBuilder();
            for (int v : row) {
                sb.append(v).append(' ');
            }
            System.out.println(sb.toString().trim());
        }

        // 행도 하나의 배열 객체이므로 변수로 받으면 별칭이 된다
        int[] last = tri[3];
        last[0] = 9;
        System.out.println("tri[3][0] = " + tri[3][0]);
    }
}

public class Main {
    public static void main(String[] args) {
        int[][] grid = new int[3][];   // 바깥 배열만 만들어지고 각 행은 null
        System.out.println("rows = " + grid.length);
        grid[0][0] = 1;
        System.out.println("도달하지 않음");
    }
}

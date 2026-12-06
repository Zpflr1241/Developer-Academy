import java.util.Arrays;

public class Main {
    public static void main(String[] args) {
        // 흔한 실수: 같은 행 객체를 모든 행에 채운다
        int[][] shared = new int[3][];
        Arrays.fill(shared, new int[2]);
        shared[0][1] = 8;
        System.out.println("shared = " + Arrays.deepToString(shared));
        System.out.println("same row : " + (shared[0] == shared[2]));

        // 올바른 방법: 행마다 새 배열을 만든다
        int[][] separate = new int[3][];
        for (int r = 0; r < separate.length; r++) {
            separate[r] = new int[2];
        }
        separate[0][1] = 8;
        System.out.println("separate = " + Arrays.deepToString(separate));
    }
}

import java.util.Arrays;

public class Main {
    public static void main(String[] args) {
        int[] src = {1, 2, 3};
        int[] viaCopyOf = Arrays.copyOf(src, 5);   // 길이 5, 나머지는 기본값
        int[] viaClone = src.clone();
        src[0] = 99;
        System.out.println("copyOf = " + Arrays.toString(viaCopyOf));
        System.out.println("clone  = " + Arrays.toString(viaClone));

        // 원소가 참조이면 복사본도 같은 객체를 공유한다 (얕은 복사)
        // int[][] 는 다음 강의에서 다루며, 여기서는 주어진 형태 그대로 쓴다
        int[][] board = {{1, 2}, {3, 4}};
        int[][] shallow = board.clone();
        shallow[0][0] = 77;
        System.out.println("board[0][0] = " + board[0][0]);

        // 깊은 복사: 안쪽 배열도 하나씩 복사한다
        int[][] deep = new int[board.length][];
        for (int i = 0; i < board.length; i++) {
            deep[i] = board[i].clone();
        }
        deep[1][1] = -4;
        System.out.println("board[1][1] = " + board[1][1]);
        System.out.println("deep[1][1]  = " + deep[1][1]);
    }
}

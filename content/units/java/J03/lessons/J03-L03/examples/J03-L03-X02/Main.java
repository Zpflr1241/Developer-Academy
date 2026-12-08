public class Main {
    public static void main(String[] args) {
        // for: continue 뒤에도 갱신식 i++가 실행된다.
        for (int i = 0; i < 6; i++) {
            if (i % 2 == 1) {
                continue;
            }
            System.out.println("for i=" + i);
        }

        // while: 갱신을 continue보다 앞에 두면 안전하다.
        int j = 0;
        while (j < 6) {
            j++;
            if (j % 2 == 0) {
                continue;
            }
            System.out.println("while j=" + j);
        }

        // while: 갱신이 continue 뒤에 있으면 k가 2에서 멈춘다.
        // 관찰을 위해 steps < 10 상한을 조건에 넣었다.
        int k = 0;
        int steps = 0;
        while (k < 6 && steps < 10) {
            steps++;
            if (k == 2) {
                continue; // k++를 건너뛴다.
            }
            System.out.println("bad k=" + k);
            k++;
        }
        System.out.println("k=" + k + " steps=" + steps);
    }
}

public class Main {
    public static void main(String[] args) {
        int i = 0;
        while (i < 3) {
            System.out.println("while 본문 i=" + i);
            i++;
        }

        for (int j = 0; j < 3; j++) {
            System.out.println("for 본문 j=" + j);
        }

        // 조건이 처음부터 거짓이면 while은 본문을 한 번도 실행하지 않는다.
        int k = 5;
        while (k < 3) {
            System.out.println("실행되지 않는다");
            k++;
        }

        // do-while은 본문을 먼저 실행하고 나서 조건을 검사한다.
        do {
            System.out.println("do-while 본문 k=" + k);
            k++;
        } while (k < 3);

        System.out.println("i=" + i + ", k=" + k);
    }
}

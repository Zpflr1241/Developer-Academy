import java.util.Arrays;

public class Main {
    public static void main(String[] args) {
        int[] values = {1, 2, 3};

        // 향상된 for의 변수 v는 원소의 복사본이다
        for (int v : values) {
            v = v * 10;
        }
        System.out.println(Arrays.toString(values));

        // 원소 자체를 바꾸려면 인덱스로 접근한다
        for (int i = 0; i < values.length; i++) {
            values[i] = values[i] * 10;
        }
        System.out.println(Arrays.toString(values));

        // 인덱스가 필요 없는 읽기 전용 순회에는 향상된 for가 적합하다
        int max = values[0];
        for (int v : values) {
            if (v > max) {
                max = v;
            }
        }
        System.out.println("max = " + max);
    }
}

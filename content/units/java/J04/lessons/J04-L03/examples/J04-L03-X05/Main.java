import java.util.Arrays;

public class Main {
    public static void main(String[] args) {
        int[] a = {3, -1, 4, 1, 5, 9, 2, 6};

        // prefix[k] = 앞에서 k개 원소의 합. prefix[0] = 0이므로 길이는 a.length + 1
        long[] prefix = new long[a.length + 1];
        for (int k = 0; k < a.length; k++) {
            prefix[k + 1] = prefix[k] + a[k];
        }
        System.out.println("prefix = " + Arrays.toString(prefix));

        // 인덱스 i..j(양 끝 포함)의 합 = prefix[j + 1] - prefix[i]
        int i = 2;
        int j = 5;
        long direct = 0;
        for (int t = i; t <= j; t++) {
            direct += a[t];
        }
        System.out.println("a[2..5] = " + (prefix[j + 1] - prefix[i]) + " (직접 합 " + direct + ")");
        System.out.println("a[0..0] = " + (prefix[1] - prefix[0]));
        System.out.println("a[0..7] = " + (prefix[a.length] - prefix[0]));

        // 원소는 int 범위 안이어도 합은 int 범위를 넘을 수 있다
        int[] big = {2_000_000_000, 2_000_000_000, -1_000_000_000};
        int intSum = 0;
        long longSum = 0;
        for (int v : big) {
            intSum += v;
            longSum += v;
        }
        System.out.println("int 누적 = " + intSum + ", long 누적 = " + longSum);
    }
}

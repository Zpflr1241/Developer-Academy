import java.util.Arrays;

public class Main {
    public static void main(String[] args) {
        // 생성만 하면 모든 원소가 타입의 기본값으로 채워진다
        int[] counts = new int[3];
        boolean[] flags = new boolean[2];
        double[] ratios = new double[2];
        String[] names = new String[2];
        System.out.println(Arrays.toString(counts));
        System.out.println(Arrays.toString(flags));
        System.out.println(Arrays.toString(ratios));
        System.out.println(Arrays.toString(names));

        // 초기화 식: 길이는 원소 개수로 결정된다
        int[] scores = {80, 95, 70, 88};
        System.out.println("length = " + scores.length);

        // 인덱스 for: 마지막 유효 인덱스는 length - 1
        int sum = 0;
        for (int i = 0; i < scores.length; i++) {
            sum += scores[i];
        }
        System.out.println("sum = " + sum);
        System.out.println("last = " + scores[scores.length - 1]);
    }
}

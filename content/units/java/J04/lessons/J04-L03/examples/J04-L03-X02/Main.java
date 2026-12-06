import java.util.Arrays;

public class Main {
    public static void main(String[] args) {
        int[] nums = {5, 3, 9, 1};
        Arrays.sort(nums);                       // 원본을 제자리에서 정렬
        System.out.println(Arrays.toString(nums));

        int[] filled = new int[4];
        Arrays.fill(filled, 7);
        System.out.println(Arrays.toString(filled));

        int[][] p = {{1, 2}, {3}};
        int[][] q = {{1, 2}, {3}};
        System.out.println("toString     : " + Arrays.toString(p).startsWith("[[I@"));
        System.out.println("deepToString : " + Arrays.deepToString(p));
        System.out.println("equals       : " + Arrays.equals(p, q));
        System.out.println("deepEquals   : " + Arrays.deepEquals(p, q));

        // binarySearch는 정렬된 배열에서만 의미가 있다
        System.out.println("index of 9   : " + Arrays.binarySearch(nums, 9));
    }
}

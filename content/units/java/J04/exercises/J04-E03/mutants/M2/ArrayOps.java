public class ArrayOps {
    /** a를 뒤집은 새 배열을 반환한다. a는 바꾸지 않는다. */
    public static int[] reversed(int[] a) {
        int[] result = new int[a.length];
        for (int i = 0; i < a.length; i++) {
            result[i] = a[a.length - 1 - i];
        }
        return result;
    }

    /** a를 왼쪽으로 k칸 회전한 새 배열을 반환한다. a는 바꾸지 않는다. */
    public static int[] rotatedLeft(int[] a, int k) {
        int n = a.length;
        int[] result = new int[n];
        if (n == 0) {
            return result;
        }
        int shift = k;
        if (shift >= n) {
            shift -= n;
        }
        for (int i = 0; i < n; i++) {
            int from = i + shift;
            if (from >= n) {
                from -= n;
            }
            result[i] = a[from];
        }
        return result;
    }
}

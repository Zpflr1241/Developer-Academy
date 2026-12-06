public class SortedArrays {
    public static int[] merge(int[] a, int[] b) {
        int[] result = new int[a.length + b.length];
        int i = 0;
        int j = 0;
        int k = 0;
        while (i < a.length && j < b.length) {
            if (a[i] <= b[j]) {
                result[k++] = a[i];
                a[i++] = 0; // 옮긴 칸을 비운다
            } else {
                result[k++] = b[j];
                b[j++] = 0;
            }
        }
        while (i < a.length) {
            result[k++] = a[i];
            a[i++] = 0;
        }
        while (j < b.length) {
            result[k++] = b[j];
            b[j++] = 0;
        }
        return result;
    }
}

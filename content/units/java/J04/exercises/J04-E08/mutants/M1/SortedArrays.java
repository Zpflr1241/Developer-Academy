public class SortedArrays {
    public static int[] merge(int[] a, int[] b) {
        int[] tmp = new int[a.length + b.length];
        int i = 0;
        int j = 0;
        int k = 0;
        while (i < a.length && j < b.length) {
            if (a[i] < b[j]) {
                tmp[k++] = a[i++];
            } else if (a[i] > b[j]) {
                tmp[k++] = b[j++];
            } else {
                tmp[k++] = a[i++];
                j++; // 같은 값이면 하나만 남긴다
            }
        }
        while (i < a.length) {
            tmp[k++] = a[i++];
        }
        while (j < b.length) {
            tmp[k++] = b[j++];
        }
        int[] result = new int[k];
        System.arraycopy(tmp, 0, result, 0, k);
        return result;
    }
}

public class SortedArrays {
    public static int[] merge(int[] a, int[] b) {
        int[] tmp = new int[a.length + b.length];
        int i = 0;
        int j = 0;
        int k = 0;
        while (i < a.length && j < b.length) {
            if (a[i] <= b[j]) {
                tmp[k++] = a[i++];
            } else {
                tmp[k++] = b[j++];
            }
        }
        while (i < a.length) {
            tmp[k++] = a[i++];
        }
        // b에 남은 원소를 옮기는 반복문이 없다
        int[] result = new int[k];
        System.arraycopy(tmp, 0, result, 0, k);
        return result;
    }
}

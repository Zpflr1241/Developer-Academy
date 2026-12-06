public class MaxFinder {
    public static int max(int[] values) {
        if (values.length == 0) {
            return 0;
        }
        int best = values[0];
        for (int i = 1; i < values.length; i++) {
            if (values[i] > best) {
                best = values[i];
            }
        }
        return best;
    }
}

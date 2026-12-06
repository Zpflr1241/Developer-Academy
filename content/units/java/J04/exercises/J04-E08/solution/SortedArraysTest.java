import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class SortedArraysTest {

    @Test
    @DisplayName("서로 겹치지 않는 두 배열을 오름차순으로 병합한다")
    void mergesInterleavedArrays() {
        int[] a = {1, 3, 5};
        int[] b = {2, 4};
        assertArrayEquals(new int[] {1, 2, 3, 4, 5}, SortedArrays.merge(a, b));
    }

    @Test
    @DisplayName("두 배열에 같은 값이 있으면 모두 결과에 남긴다")
    void keepsDuplicatesFromBothArrays() {
        assertArrayEquals(new int[] {1, 2, 2, 2, 3}, SortedArrays.merge(new int[] {1, 2}, new int[] {2, 2, 3}));
    }

    @Test
    @DisplayName("한 배열 안의 중복 값도 모두 남긴다")
    void keepsDuplicatesInsideOneArray() {
        assertArrayEquals(new int[] {4, 4, 4, 7}, SortedArrays.merge(new int[] {4, 4, 4}, new int[] {7}));
    }

    @Test
    @DisplayName("첫 번째 배열이 먼저 끝나면 두 번째 배열의 나머지를 이어 붙인다")
    void appendsRemainderOfSecondArray() {
        assertArrayEquals(new int[] {1, 2, 3, 4}, SortedArrays.merge(new int[] {1, 2}, new int[] {3, 4}));
    }

    @Test
    @DisplayName("두 번째 배열이 먼저 끝나면 첫 번째 배열의 나머지를 이어 붙인다")
    void appendsRemainderOfFirstArray() {
        assertArrayEquals(new int[] {1, 2, 3, 4}, SortedArrays.merge(new int[] {3, 4}, new int[] {1, 2}));
    }

    @Test
    @DisplayName("첫 번째 배열이 비어 있으면 두 번째 배열의 내용을 담은 새 배열을 반환한다")
    void firstEmptyReturnsCopyOfSecond() {
        int[] b = {1, 2, 3};
        int[] result = SortedArrays.merge(new int[0], b);
        assertArrayEquals(new int[] {1, 2, 3}, result);
        assertNotSame(b, result);
    }

    @Test
    @DisplayName("두 번째 배열이 비어 있으면 첫 번째 배열의 내용을 담은 새 배열을 반환한다")
    void secondEmptyReturnsCopyOfFirst() {
        int[] a = {1, 2, 3};
        int[] result = SortedArrays.merge(a, new int[0]);
        assertArrayEquals(new int[] {1, 2, 3}, result);
        assertNotSame(a, result);
    }

    @Test
    @DisplayName("두 배열이 모두 비어 있으면 길이 0인 배열을 반환한다")
    void bothEmptyReturnsEmpty() {
        int[] result = SortedArrays.merge(new int[0], new int[0]);
        assertEquals(0, result.length);
    }

    @Test
    @DisplayName("입력 배열의 내용을 변경하지 않는다")
    void doesNotModifyInputs() {
        int[] a = {1, 4, 9};
        int[] b = {2, 4, 10};
        SortedArrays.merge(a, b);
        assertArrayEquals(new int[] {1, 4, 9}, a);
        assertArrayEquals(new int[] {2, 4, 10}, b);
    }

    @Test
    @DisplayName("int 전체 범위의 값(MIN_VALUE, MAX_VALUE)도 올바르게 정렬한다")
    void handlesExtremeValues() {
        int[] a = {0, Integer.MAX_VALUE};
        int[] b = {Integer.MIN_VALUE, -1, Integer.MAX_VALUE};
        assertArrayEquals(
                new int[] {Integer.MIN_VALUE, -1, 0, Integer.MAX_VALUE, Integer.MAX_VALUE},
                SortedArrays.merge(a, b));
    }

    @Test
    @DisplayName("음수 값이 있어도 오름차순으로 병합한다")
    void mergesNegativeValues() {
        assertArrayEquals(new int[] {-9, -5, -2, 0, 3},
                SortedArrays.merge(new int[] {-9, -2}, new int[] {-5, 0, 3}));
    }
}

import React from 'react';
import {
  Modal,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { VLIST_MANUAL_TESTS_TEXT } from './VListManualTestsContent';
// Manual checklist source: ./VLIST_MANUAL_TESTS.md (copy into VListManualTestsContent.ts)

type Props = {
  visible: boolean;
  onClose: () => void;
};

export function VListManualTestsModal({ visible, onClose }: Props) {
  return (
    <Modal visible={visible} animationType="slide" onRequestClose={onClose}>
      <View style={S.root}>
        <View style={S.header}>
          <Text style={S.title}>V-List manual tests</Text>
          <Pressable onPress={onClose} style={S.closeBtn}>
            <Text style={S.closeText}>Close</Text>
          </Pressable>
        </View>
        <ScrollView style={S.scroll} contentContainerStyle={S.scrollContent}>
          <Text style={S.body}>{VLIST_MANUAL_TESTS_TEXT}</Text>
        </ScrollView>
      </View>
    </Modal>
  );
}

const S = StyleSheet.create({
  root:           { flex: 1, backgroundColor: '#0a0a0a' },
  header:         { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between',
                    paddingHorizontal: 16, paddingVertical: 12, borderBottomWidth: StyleSheet.hairlineWidth,
                    borderBottomColor: '#333', paddingTop: 48 },
  title:          { color: '#4ade80', fontSize: 16, fontWeight: '700' },
  closeBtn:       { paddingHorizontal: 12, paddingVertical: 6, backgroundColor: '#222', borderRadius: 6 },
  closeText:      { color: '#ccc', fontSize: 13, fontWeight: '600' },
  scroll:         { flex: 1 },
  scrollContent:  { padding: 16, paddingBottom: 40 },
  body:           { color: '#ccc', fontSize: 12, lineHeight: 18, fontFamily: 'Menlo' },
});

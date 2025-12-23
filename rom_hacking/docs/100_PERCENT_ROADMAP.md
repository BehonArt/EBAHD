# Roadmap to 100% SEQ Format Understanding

**Current**: 75%  
**Target**: 100%  
**Strategy**: Systematic decoding + Testing

---

## 🎯 What We Know (75%)

### ✅ Confirmed
1. **Header structure** (90%)
   - 128 bytes
   - Key offsets identified
   - Constants found

2. **Timing format** (80%)
   - Delta-encoded uint8
   - Base time from pre-roll
   - Successfully decoding times

3. **Coordinate format** (60%)
   - uint16 pairs (x, y)
   - Valid DS screen range
   - Found in opcode data

4. **Opcode structure** (70%)
   - Format: opcode + length + data
   - Common opcodes identified
   - Variable-length data

### ⚠️ Partially Known
1. **Note types** (30%)
   - Structure exists
   - Not yet decoded

2. **Opcodes meanings** (50%)
   - Structure known
   - Functions unknown

3. **Full data section** (40%)
   - Partial decoding
   - Need full structure

---

## 🔍 What We Need to Discover (25%)

### 1. Opcode Meanings (High Priority)
**Goal**: Understand what each opcode does

**Methods**:
- Compare opcodes across different note types
- Test modifications to each opcode
- Analyze opcode data patterns
- Map opcodes to game behavior

**Hypotheses to Test**:
- 0x00 = Standard note (circle)
- 0x01 = Extended note (slider/spinner?)
- 0x02 = Special command
- 0x10 = Sequence marker
- 0x40 = Complex structure

### 2. Note Type Encoding (High Priority)
**Goal**: Identify circle vs slider vs spinner

**Methods**:
- Compare files with different note types
- Analyze opcode data for type indicators
- Test modifications
- Compare with known chart data

### 3. Slider/Spinner Structure (Medium Priority)
**Goal**: Understand complex note types

**Methods**:
- Find slider/spinner examples
- Analyze their opcode data
- Map path/rotation data
- Test modifications

### 4. Full Data Section Decoding (Medium Priority)
**Goal**: Decode entire file correctly

**Methods**:
- Understand opcode-delta relationship
- Decode all sections
- Validate note count
- Match to known data

### 5. Coordinate Encoding (Low Priority)
**Goal**: Understand exact coordinate placement

**Methods**:
- Map coordinates to opcodes
- Understand coordinate timing
- Test position modifications

---

## 🛠️ Tools Needed

### Created ✅
- Complete decoder
- Opcode mapper
- Delta time decoder
- Comparison tools

### Needed ⏳
- Opcode meaning tester
- Note type identifier
- Slider/spinner decoder
- Full file validator

---

## 🎯 Testing Strategy

### Phase 1: Opcode Testing
1. Modify opcode 0x00 data → Test
2. Modify opcode 0x01 data → Test
3. Compare results
4. Document findings

### Phase 2: Note Type Testing
1. Identify circle notes
2. Identify slider notes
3. Identify spinner notes
4. Map to opcodes

### Phase 3: Validation
1. Decode full file
2. Compare with known data
3. Verify note count
4. Verify timings

---

## 📊 Success Criteria

### 100% Understanding When:
- [ ] All opcodes mapped to functions
- [ ] All note types decoded
- [ ] Slider/spinner format understood
- [ ] Full file decodes correctly
- [ ] Can encode JSON → SEQ
- [ ] Can modify any note property
- [ ] Format specification complete

---

**Status**: 75% → Working toward 100%! 🚀


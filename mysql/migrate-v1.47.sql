-- PUSHUP v1.47：给 profiles 加图片头像字段
-- 老库执行这一句即可（新库直接用 schema.sql 就是完整结构）
ALTER TABLE `profiles`
  ADD COLUMN `avatar` VARCHAR(191) NOT NULL DEFAULT ''
  COMMENT '图片头像相对路径，空=用 emoji'
  AFTER `emoji`;
